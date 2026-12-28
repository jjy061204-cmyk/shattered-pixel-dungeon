/*
 * Shattered Pixel Dungeon 모드: 도박사 갑옷 기술 '야바위' (12-29, 사용자 요청 — 룰렛 말고 다른 것)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.gambler;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.AllyBuff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Amok;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Charm;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Dread;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Invisibility;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Sleep;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Terror;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Vertigo;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.ArmorAbility;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.NPC;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.ClassArmor;
import com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfTeleportation;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.FaceCardSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.HeroIcon;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.BArray;
import com.watabou.utils.Bundle;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;

import java.util.ArrayList;

//엎은 카드 여러 장 사이로 몸을 숨김: 영웅은 고른 자리로 옮겨 가 잠깐 은신하고, 있던 자리와 그 둘레에는 엎은 카드가 남음
//적은 카드를 영웅으로 알고 때리며, 뒤집힌 카드는 조커라서 터짐
public class ShellGame extends ArmorAbility {

	{
		baseChargeUse = 35f;
	}

	private static final int HIDE = 2;       //은신 턴
	private static final int REACH = 6;

	@Override
	public String targetingPrompt() {
		return Messages.get( this, "prompt" );
	}

	@Override
	public boolean useTargeting() {
		return false;
	}

	@Override
	protected void activate( ClassArmor armor, Hero hero, Integer target ) {
		if (target == null) return;
		if (hero.rooted){
			PixelScene.shake( 1, 1f );
			return;
		}
		PathFinder.buildDistanceMap( hero.pos, BArray.or( Dungeon.level.passable, Dungeon.level.avoid, null ), REACH );
		if (target == hero.pos || PathFinder.distance[target] == Integer.MAX_VALUE
				|| !Dungeon.level.heroFOV[target] || Actor.findChar( target ) != null){
			GLog.w( Messages.get( this, "bad_cell" ) );
			return;
		}

		armor.charge -= chargeUse( hero );
		armor.updateQuickslot();

		//앞서 깔아 둔 카드는 거둠
		for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )) if (m instanceof FaceCard) ((FaceCard) m).fold();

		int from = hero.pos;
		CellEmitter.get( from ).burst( Speck.factory( Speck.WOOL ), 6 );
		ScrollOfTeleportation.appear( hero, target );
		Sample.INSTANCE.play( Assets.Sounds.PUFF );
		Dungeon.level.occupyCell( hero );

		//카드: 있던 자리에 하나, 그 둘레 2타일 안에 나머지
		int pts = hero.pointsInTalent( Talent.EXTRA_SHELLS );
		int count = 2 + pts / 2 + (pts % 2 == 1 && Random.Int( 2 ) == 0 ? 1 : 0);
		ArrayList<Integer> spots = new ArrayList<>();
		PathFinder.buildDistanceMap( from, Dungeon.level.passable, 2 );
		for (int i = 0; i < Dungeon.level.length(); i++){
			if (i != from && PathFinder.distance[i] <= 2 && Actor.findChar( i ) == null) spots.add( i );
		}
		Random.shuffle( spots );
		if (Actor.findChar( from ) == null) spots.add( 0, from );
		ArrayList<FaceCard> cards = new ArrayList<>();
		for (int i = 0; i < count && i < spots.size(); i++){
			FaceCard c = new FaceCard();
			c.pos = spots.get( i );
			GameScene.add( c );
			Dungeon.level.occupyCell( c );
			CellEmitter.get( c.pos ).burst( Speck.factory( Speck.LIGHT ), 3 );
			cards.add( c );
		}

		//쫓던 적은 저마다 가장 가까운 카드를 영웅으로 앎
		Buff.prolong( hero, Invisibility.class, HIDE + hero.pointsInTalent( Talent.SHELL_FEINT ) );
		for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )){
			if (m.alignment != Char.Alignment.ENEMY || m.state != m.HUNTING) continue;
			FaceCard near = null;
			for (FaceCard c : cards){
				if (near == null || Dungeon.level.trueDistance( m.pos, c.pos ) < Dungeon.level.trueDistance( m.pos, near.pos )) near = c;
			}
			if (near != null) m.aggro( near );
		}
		Dungeon.observe();
		GameScene.updateFog();
		hero.spendAndNext( Actor.TICK );
	}

	@Override
	public int icon() {
		return HeroIcon.SHELL_GAME;
	}

	@Override
	public Talent[] talents() {
		return new Talent[]{ Talent.EXTRA_SHELLS, Talent.JOKER_BOMB, Talent.SHELL_FEINT, Talent.HEROIC_ENERGY };
	}

	//엎어 둔 카드
	public static class FaceCard extends NPC {

		private static final int TURNS = 8;

		private int left = TURNS;
		private boolean folded = false;

		{
			spriteClass = FaceCardSprite.class;
			defenseSkill = 0;
			alignment = Alignment.ALLY;
			properties.add( Property.INORGANIC );
			HP = HT = 8 + (Dungeon.hero == null ? 1 : Dungeon.hero.lvl / 2);

			immunities.add( Dread.class );
			immunities.add( Terror.class );
			immunities.add( Amok.class );
			immunities.add( Charm.class );
			immunities.add( Sleep.class );
			immunities.add( AllyBuff.class );
		}

		public static int min(){ return Math.round( 10 * bust() ); }
		public static int max(){ return Math.round( 18 * bust() ); }

		private static float bust(){
			return 1f + 0.25f * (Dungeon.hero == null ? 0 : Dungeon.hero.pointsInTalent( Talent.JOKER_BOMB ));
		}

		@Override
		protected boolean act() {
			if (--left <= 0){
				fold();
				return true;
			}
			spend( TICK );
			return true;
		}

		//조용히 걷힘
		void fold(){
			folded = true;
			die( null );
		}

		@Override
		public void die( Object cause ) {
			super.die( cause );
			if (folded || Dungeon.level == null) return;
			folded = true;
			//뒤집어 보니 조커: 맞닿은 적에게 피해와 현기증
			CellEmitter.center( pos ).burst( Speck.factory( Speck.STAR ), 8 );
			Sample.INSTANCE.play( Assets.Sounds.BLAST, 0.6f, 1.5f );
			for (int i : PathFinder.NEIGHBOURS8){
				Char ch = Actor.findChar( pos + i );
				if (ch == null || ch.alignment != Alignment.ENEMY || !ch.isAlive()) continue;
				ch.damage( Hero.heroDamageIntRange( min(), max() ), new ShellGame() );
				if (ch.isAlive()) Buff.prolong( ch, Vertigo.class, 3f );
			}
		}

		//영웅이 누르면 자리를 바꾸지 않고 걷음
		@Override
		public boolean interact( Char c ) {
			if (c != Dungeon.hero) return super.interact( c );
			fold();
			Dungeon.hero.spendAndNext( TICK );
			return true;
		}

		private static final String LEFT = "left";

		@Override
		public void storeInBundle( Bundle bundle ) {
			super.storeInBundle( bundle );
			bundle.put( LEFT, left );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ) {
			super.restoreFromBundle( bundle );
			left = bundle.getInt( LEFT );
		}
	}
}
