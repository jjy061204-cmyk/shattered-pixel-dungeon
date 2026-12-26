/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 소환사 갑옷 능력 '전설 현현' (12-26): 아직 계약하지 못한 5성 전설까지, 이름을 불러 잠시 이 세계에 세움.
 *  나타난 전설은 소환서에 들지 않고 시간이 지나면 돌아감
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.summoner;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Invisibility;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.ArmorAbility;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.TamerPartner;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.LegendVoice;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonMob;
import com.shatteredpixel.shatteredpixeldungeon.effects.VioletRingFX;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.ClassArmor;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.shatteredpixel.shatteredpixeldungeon.ui.HeroIcon;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndOptions;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.noosa.tweeners.AlphaTweener;
import com.watabou.utils.Bundle;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;
import com.watabou.utils.Reflection;

import java.util.ArrayList;
import java.util.HashSet;

public class LegendCall extends ArmorAbility {

	{
		baseChargeUse = 50f;
	}

	public static final int TURNS = 12;
	private static final int SKILLS = 3;       //나타난 전설이 이미 익히고 있는 기술 수

	private static int turns( Hero hero ){ return TURNS + 2 * hero.pointsInTalent( Talent.LINGERING_LEGEND ); }

	private static ArrayList<Integer> room( Hero hero ){
		ArrayList<Integer> cells = new ArrayList<>();
		for (int n : PathFinder.NEIGHBOURS8){
			int c = hero.pos + n;
			if (Dungeon.level.passable[c] && !Dungeon.level.avoid[c] && Actor.findChar( c ) == null) cells.add( c );
		}
		return cells;
	}

	@Override
	protected void activate( final ClassArmor armor, final Hero hero, Integer target ){
		if (room( hero ).isEmpty()){
			GLog.w( Messages.get( this, "no_room" ) );
			return;
		}
		//지금 이 층에 나와 있는 전설은 뺌
		HashSet<String> skip = new HashSet<>();
		for (Mob m : Dungeon.level.mobs) if (m instanceof SummonMob) skip.add( m.getClass().getName() );
		final ArrayList<Class<? extends SummonMob>> names = new ArrayList<>();
		int n = 1 + hero.pointsInTalent( Talent.NAMED_LEGEND );
		while (names.size() < n){
			Class<? extends SummonMob> c = SummonMob.random( 5, skip );
			if (c == null) break;
			names.add( c );
			skip.add( c.getName() );
		}
		if (names.isEmpty()){
			GLog.w( Messages.get( this, "none" ) );
			return;
		}
		if (names.size() == 1){
			call( armor, hero, names.get( 0 ) );
			return;
		}
		//이름을 앎: 떠오른 이름 가운데 하나를 고름 (고르지 않고 닫을 수는 없음 — 다시 열어 바꾸지 못하게)
		String[] options = new String[names.size()];
		for (int i = 0; i < options.length; i++) options[i] = Messages.titleCase( Messages.get( names.get( i ), "name" ) );
		GameScene.show( new WndOptions( new HeroIcon( this ), Messages.titleCase( name() ), Messages.get( this, "choose" ), options ){
			@Override
			protected void onSelect( int index ){
				LegendCall.this.call( armor, hero, names.get( index ) );
			}
			@Override
			public void onBackPressed(){}
		} );
	}

	private void call( ClassArmor armor, Hero hero, Class<? extends SummonMob> cls ){
		ArrayList<Integer> cells = room( hero );
		Mob m = TamerPartner.create( cls, TamerPartner.levelCap(), -1, null, false, null );
		if (m == null || cells.isEmpty()) return;
		armor.charge -= chargeUse( hero );
		armor.updateQuickslot();
		Invisibility.dispel();

		TamerPartner.Bond b = TamerPartner.bond( m );
		b.stars = 5;
		ArrayList<TamerPartner.Skill> known = new ArrayList<>();
		for (TamerPartner.Skill s : TamerPartner.learnable( m )) if (TamerPartner.learnLevel( m, s ) <= b.level) known.add( s );
		while (known.size() > SKILLS) known.remove( Random.Int( known.size() ) );
		b.skills.addAll( known );
		b.refreshHT();
		m.HP = m.HT;

		//싸우는 적이 있으면 그쪽 칸에
		int at = cells.get( Random.Int( cells.size() ) );
		Char foe = null;
		for (Mob e : Dungeon.level.mobs){
			if (e.alignment == Char.Alignment.ENEMY && e.isAlive() && Dungeon.level.heroFOV[e.pos]
					&& (foe == null || Dungeon.level.distance( e.pos, hero.pos ) < Dungeon.level.distance( foe.pos, hero.pos ))) foe = e;
		}
		if (foe != null) for (int c : cells) if (Dungeon.level.trueDistance( c, foe.pos ) < Dungeon.level.trueDistance( at, foe.pos )) at = c;

		Manifest mf = new Manifest();
		mf.left = mf.full = turns( hero );
		mf.attachTo( m );
		m.pos = at;
		GameScene.add( m );
		Dungeon.level.occupyCell( m );
		if (foe != null) m.aggro( foe );

		VioletRingFX.circle( at );
		if (m.sprite != null){
			m.sprite.alpha( 0f );
			m.sprite.parent.add( new AlphaTweener( m.sprite, 1f, 0.5f ) );
			VioletRingFX.burst( m.sprite.center(), true );
		}
		Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 1f, 0.7f );
		Sample.INSTANCE.play( Assets.Sounds.LEVELUP, 0.8f, 0.8f );
		GLog.h( Messages.get( this, "called", m.name(), mf.left ) );
		LegendVoice.say( m, LegendVoice.APPEAR );

		//강림의 충격: 둘레의 적에게 피해
		int shock = hero.pointsInTalent( Talent.ENTRANCE );
		if (shock > 0){
			for (Mob e : Dungeon.level.mobs.toArray( new Mob[0] )){
				if (e.alignment != Char.Alignment.ENEMY || !e.isAlive() || Dungeon.level.distance( e.pos, at ) > 2) continue;
				e.damage( Random.NormalIntRange( 5 * shock, 10 * shock ), this );
				if (e.sprite != null) e.sprite.flash();
			}
			PixelScene.shake( 3, 0.4f );
			Sample.INSTANCE.play( Assets.Sounds.BLAST, 0.7f, 0.8f );
		}
		hero.sprite.operate( hero.pos );
		hero.spendAndNext( Actor.TICK );
	}

	@Override
	public int icon(){ return HeroIcon.LEGEND_CALL; }

	@Override
	public Talent[] talents(){
		return new Talent[]{ Talent.LINGERING_LEGEND, Talent.ENTRANCE, Talent.NAMED_LEGEND, Talent.HEROIC_ENERGY };
	}

	//잠시 나타난 전설
	public static class Manifest extends Buff {

		{
			type = buffType.POSITIVE;
			revivePersists = true;
		}

		private int left = 1, full = 1;

		@Override
		public boolean act(){
			if (--left <= 0 && target.isAlive()){
				if (target.sprite != null && Dungeon.level.heroFOV[target.pos]){
					VioletRingFX.burst( target.sprite.center(), true );
					Sample.INSTANCE.play( Assets.Sounds.TELEPORT, 0.8f, 0.7f );
				}
				GLog.i( Messages.get( LegendCall.class, "left", target.name() ) );
				target.die( null );
				return true;
			}
			spend( TICK );
			return true;
		}

		@Override
		public int icon(){ return BuffIndicator.UPGRADE; }

		@Override
		public void tintIcon( Image icon ){ icon.hardlight( 1.4f, 1.1f, 0.4f ); }

		@Override
		public float iconFadePercent(){ return Math.max( 0, (full - left) / (float) full ); }

		@Override
		public String iconTextDisplay(){ return Integer.toString( left ); }

		@Override
		public String desc(){ return Messages.get( this, "desc", left ); }

		private static final String LEFT = "left", FULL = "full";

		@Override
		public void storeInBundle( Bundle bundle ){
			super.storeInBundle( bundle );
			bundle.put( LEFT, left );
			bundle.put( FULL, full );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ){
			super.restoreFromBundle( bundle );
			left = Math.max( 1, bundle.getInt( LEFT ) );
			full = Math.max( 1, bundle.getInt( FULL ) );
		}
	}
}
