/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 용의 뿔: 붉은 고룡이 쓰러지며 하나 남기는 합성 재료 (장검·특대검·화염 폭발의 마법 막대 가운데 하나에)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.wands;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Blindness;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.FlavourBuff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Vulnerable;
import com.shatteredpixel.shatteredpixeldungeon.effects.ArmsFX;
import com.shatteredpixel.shatteredpixeldungeon.effects.Beam;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.PurpleParticle;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.MagesStaff;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Callback;
import com.watabou.utils.Random;
import java.util.ArrayList;

/*
 * 모드: 빛과 어둠의 마법 막대 — 굴절광 + 붕괴의 마법 막대 + 빛과 어둠의 파편 (items/Synthesis, 재료 셋)
 *  쏠 때마다 빛과 어둠이 번갈아 나감. 둘 다 적과 벽을 꿰뚫음
 *   빛: 앞을 밝히고 눈을 멀게 하며, 마지막으로 꿰뚫은 적에게서 둘로 갈라짐(절반)
 *   어둠: 옆 칸의 적까지 삼키고(절반) 취약하게 함
 *  반대되는 힘에 맞았던 적이 다시 맞으면 두 힘이 맞부딪혀 절반의 피해를 더 줌
 */
public class WandOfLightAndDark extends WandOfDisintegration {

	private boolean dark = false;

	{
		image = ItemSpriteSheet.WAND_LIGHT_DARK;
	}

	@Override
	public int min( int lvl ){
		return 3+lvl;
	}

	@Override
	public int max( int lvl ){
		return 10+4*lvl;
	}

	private void turn( boolean toDark ){
		dark = toDark;
		image = ItemSpriteSheet.WAND_LIGHT_DARK + (dark ? 1 : 0);
	}

	@Override
	public void onZap( Ballistica beam ) {
		boolean now = dark;
		int dist = Math.min( distance(), beam.dist );
		ArrayList<Char> hit = WandOfDestruction.along( curUser, beam, dist ), half = new ArrayList<>();

		if (!now){
			WandOfPrismaticLight.affectMap( beam, dist );
			WandOfPrismaticLight.lightUp( curUser, buffedLvl() );
		}
		super.onZap( beam );

		if (now) half = WandOfDestruction.beside( curUser, beam, dist, hit );
		else if (!hit.isEmpty()) half = WandOfPrism.refract( curUser, hit.get( hit.size()-1 ).pos, hit, 2, 0 );
		for (Char ch : half){
			ch.sprite.centerEmitter().burst( now ? PurpleParticle.BURST : Speck.factory( Speck.LIGHT ), 4 );
			ch.damage( Math.round( damageRoll()*0.5f ), this );
		}

		hit.addAll( half );
		for (Char ch : hit){
			if (!ch.isAlive()) continue;
			if (now) Buff.prolong( ch, Vulnerable.class, WandOfDestruction.VULNERABLE );
			else Buff.prolong( ch, Blindness.class, 2f + buffedLvl()*0.333f );

			Mark m = ch.buff( Mark.class );
			if (m != null && m.dark != now){
				ArmsFX.ring( ArmsFX.POLAR, ch.sprite );
				Sample.INSTANCE.play( Assets.Sounds.BLAST, 0.5f, 1.6f );
				ch.damage( Math.round( damageRoll()*0.5f ), this );
				if (!ch.isAlive()) continue;
			}
			Buff.prolong( ch, Mark.class, Mark.DURATION ).dark = now;
		}

		turn( !now );
		updateQuickslot();
	}

	@Override
	public void fx( Ballistica beam, Callback callback ) {
		int cell = beam.path.get( Math.min( beam.dist, distance() ) );
		curUser.sprite.parent.add( dark
				? new Beam.RuinRay( curUser.sprite.center(), DungeonTilemap.raisedTileCenterToWorld( cell ) )
				: new Beam.LightRay( curUser.sprite.center(), DungeonTilemap.raisedTileCenterToWorld( cell ) ) );
		Sample.INSTANCE.play( Assets.Sounds.RAY, 1f, dark ? 0.7f : 1.2f );
		callback.call();
	}

	@Override
	public String statsDesc() {
		return super.statsDesc() + "\n\n" + Messages.get( this, dark ? "next_dark" : "next_light" );
	}

	@Override
	public void staffFx( MagesStaff.StaffParticle particle ) {
		super.staffFx( particle );
		particle.color( Random.Int( 2 ) == 0 ? 0xFFFFFF : 0x5D478F );
	}

	private static final String DARK = "dark";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( DARK, dark );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		turn( bundle.getBoolean( DARK ) );
	}

	//빛이나 어둠에 맞은 자국. 다음에 반대되는 힘에 맞으면 터짐
	public static class Mark extends FlavourBuff {

		public static final float DURATION = 10f;

		public boolean dark = false;

		{
			type = buffType.NEUTRAL;
		}

		@Override
		public int icon() {
			return BuffIndicator.LIGHT;
		}

		@Override
		public void tintIcon( Image icon ) {
			if (dark) icon.hardlight( 0.55f, 0.4f, 0.85f );
			else icon.hardlight( 1f, 1f, 1f );
		}

		@Override
		public float iconFadePercent() {
			return Math.max( 0, (DURATION - visualcooldown()) / DURATION );
		}

		@Override
		public String name() {
			return Messages.get( this, dark ? "name_dark" : "name_light" );
		}

		@Override
		public String desc() {
			return Messages.get( this, dark ? "desc_dark" : "desc_light", dispTurns() );
		}

		@Override
		public void storeInBundle( Bundle bundle ) {
			super.storeInBundle( bundle );
			bundle.put( DARK, dark );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ) {
			super.restoreFromBundle( bundle );
			dark = bundle.getBoolean( DARK );
		}
	}
}
