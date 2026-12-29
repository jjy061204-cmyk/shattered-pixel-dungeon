/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 유물수집가 갑옷 능력 '유물 폭주': 지닌 유물 하나를 골라 폭주시킴 (12-30, 사용자 요청). 효과는 모두 buffs/RelicRage에
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.collector;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Invisibility;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.RelicRage;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Belongings;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.CollectorBonus;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.ArmorAbility;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.Splash;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.ClassArmor;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.Artifact;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.LiquidGold;
import com.shatteredpixel.shatteredpixeldungeon.items.bags.Bag;
import com.shatteredpixel.shatteredpixeldungeon.items.summoner.ContractRing;
import com.shatteredpixel.shatteredpixeldungeon.items.summoner.ContractSeal;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.HeroIcon;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndBag;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndOptions;
import com.watabou.noosa.audio.Sample;

public class RelicOverload extends ArmorAbility {

	{
		baseChargeUse = 50f;
	}

	public static boolean can( Item item ){
		return item instanceof Artifact && !((Artifact) item).resting() && !(item instanceof ContractSeal) && !(item instanceof ContractRing);
	}

	@Override
	protected void activate( final ClassArmor armor, final Hero hero, Integer target ){
		if (hero.buff( RelicRage.class ) != null){
			GLog.w( Messages.get( this, "already" ) );
			return;
		}
		GameScene.selectItem( new WndBag.ItemSelector() {
			@Override
			public String textPrompt(){ return Messages.get( RelicOverload.class, "prompt" ); }

			@Override
			public Class<? extends Bag> preferredBag(){ return Belongings.Backpack.class; }

			@Override
			public boolean itemSelectable( Item item ){ return can( item ); }

			@Override
			public void onSelect( Item item ){
				if (item != null && can( item )) ask( armor, hero, (Artifact) item );
			}
		} );
	}

	private void ask( final ClassArmor armor, final Hero hero, final Artifact a ){
		RelicRage.Kind k = RelicRage.Kind.of( a );
		boolean safe = a.gilded() || a instanceof LiquidGold;
		GameScene.show( new WndOptions( new ItemSprite( a ), k.title(),
				k.desc( hero ) + "\n\n" + Messages.get( this, safe ? "warn_gilded" : "warn", k.turns, Math.round( k.turns * coolingMult( hero ) ) ),
				Messages.get( this, "yes" ), Messages.get( this, "no" ) ){
			@Override
			protected void onSelect( int index ){
				if (index == 0) unleash( armor, hero, a );
			}
		} );
	}

	private void unleash( ClassArmor armor, Hero hero, Artifact a ){
		if (!hero.ready || !hero.belongings.contains( a ) || hero.buff( RelicRage.class ) != null || armor.charge < chargeUse( hero )) return;
		armor.charge -= chargeUse( hero );
		armor.updateQuickslot();
		Invisibility.dispel();
		Class<? extends Artifact> cls = a.getClass();
		RelicRage.start( hero, a );
		Talent.onArtifactUsed( hero );
		CollectorBonus.onUse( hero, cls );
		hero.sprite.operate( hero.pos );
		Splash.at( hero.sprite.center(), RelicRage.Kind.of( a ).color, 20 );
		PixelScene.shake( 2, 0.4f );
		Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 1f, 0.8f );
		Sample.INSTANCE.play( Assets.Sounds.DEGRADE, 0.7f, 1.3f );
		GLog.p( Messages.get( this, "started", a.name() ) );
		hero.spendAndNext( 1f );
	}

	//빠른 냉각: 도금한 유물이 식는 시간 -15/30/45/60%
	public static float coolingMult( Hero hero ){
		return 1f - 0.15f * hero.pointsInTalent( Talent.QUICK_COOLING );
	}

	//유물의 잔해: 파괴된 유물이 연금술 에너지 8/16/24/32를 남김
	public static void shards( Hero hero ){
		int n = 8 * hero.pointsInTalent( Talent.RELIC_SHARDS );
		if (n <= 0) return;
		Dungeon.energy += n;
		if (hero.sprite != null) hero.sprite.showStatusWithIcon( 0x44CCFF, Integer.toString( n ), FloatingText.ENERGY );
	}

	//마지막 섬광: 폭주가 끝나는 순간 보이는 모든 적에게 피해
	public static void lastLight( Hero hero, int color ){
		int p = hero.pointsInTalent( Talent.LAST_FLASH );
		if (p <= 0 || Dungeon.level == null) return;
		GameScene.flash( 0x60000000 | color );
		Sample.INSTANCE.play( Assets.Sounds.BLAST );
		for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )){
			if (m.alignment != Char.Alignment.ENEMY || !m.isAlive() || !Dungeon.level.heroFOV[m.pos]) continue;
			if (m.sprite != null) Splash.at( m.sprite.center(), color, 8 );
			m.damage( flash( hero, p ), new LastFlash() );
		}
	}

	private static int flash( Hero hero, int p ){ return p * (3 + hero.lvl / 2); }

	public static class LastFlash {}

	@Override
	public int icon(){ return HeroIcon.RELIC_OVERLOAD; }

	@Override
	public Talent[] talents(){
		return new Talent[]{ Talent.QUICK_COOLING, Talent.RELIC_SHARDS, Talent.LAST_FLASH, Talent.HEROIC_ENERGY };
	}
}
