/*
 * Shattered Pixel Dungeon 모드: 마스터의 6성 전설 장비 (골동품 경매)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.artifacts;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Adrenaline;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Barrier;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Bless;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Blindness;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Cripple;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Haste;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Hex;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Vulnerable;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Weakness;
import com.shatteredpixel.shatteredpixeldungeon.actors.elemental.ElementalDamage;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.Gold;
import com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Random;

//포르투나의 금화 (전설 유물, 마스터의 6성 · 골동품 경매)
//행운의 여신의 별이 새겨진 커다란 금화. 처음부터 +10으로 나오며 더 강화되지 않음.
// - 공격이 적에게 맞을 때마다 그 적에게 소량의 황금 속성 피해 (정령사의 속성 피해: ElementalDamage.Gold)
// - 맞힐 때마다 30% 확률로 금화가 굴러 무작위 행운이 터짐 (돌파 단계마다 확률 +10%)
//   자신: 축복 · 가속 · 황금 보호막 · 회복 · 아드레날린
//   적: 약화 · 취약 · 불구 · 실명 · 저주
//   덤: 금화가 쏟아짐 · 잭팟(황금 피해 4배)
public class FortunaCoin extends Artifact {

	public static final float LUCK_CHANCE = 0.30f;
	public static final int EFFECTS = 12;

	{
		image = ItemSpriteSheet.FORTUNA_COIN;
		levelCap = 10;
		bones = false;
		unique = true;
	}

	@Override
	protected ArtifactBuff passiveBuff() {
		return new Fortune();
	}

	private static Fortune active( Hero hero ){
		if (hero == null) return null;
		Fortune f = hero.buff( Fortune.class );
		return (f == null || f.isCursed()) ? null : f;
	}

	//황금 피해: 2 ~ 4 + 층/4 (소량)
	public static int goldDamage(){
		return Random.NormalIntRange( 2, 4 + Dungeon.depth / 4 );
	}

	//영웅의 공격이 맞았을 때 (Hero.attackProc)
	public static int onHeroAttack( Hero hero, Char enemy, int damage ){
		Fortune f = active( hero );
		if (f == null || enemy == null || !enemy.isAlive()) return damage;
		FortunaCoin coin = f.coin();

		ElementalDamage.hit( enemy, goldDamage(), new ElementalDamage.Gold() );
		if (enemy.sprite != null && enemy.sprite.visible){
			enemy.sprite.emitter().burst( Speck.factory( Speck.COIN ), 3 );
		}
		if (!enemy.isAlive()) return damage;

		if (Random.Float() < Gacha.luck( coin, LUCK_CHANCE )){
			fortune( hero, enemy, Random.Int( EFFECTS ) );
		}
		return damage;
	}

	private static void fortune( Hero hero, Char enemy, int roll ){
		boolean onHero = roll < 5;
		String key = "luck_" + roll;
		switch (roll){
			case 0: Buff.prolong( hero, Bless.class, 6f ); break;
			case 1: Buff.prolong( hero, Haste.class, 3f ); break;
			case 2: Buff.affect( hero, Barrier.class ).incShield( 4 + Dungeon.depth / 2 ); break;
			case 3: {
				int heal = Math.max( 1, Math.round( hero.HT * 0.06f ) );
				hero.HP = Math.min( hero.HT, hero.HP + heal );
				hero.sprite.showStatusWithIcon( 0x00FF00, Integer.toString( heal ), FloatingText.HEALING );
				break;
			}
			case 4: Buff.prolong( hero, Adrenaline.class, 4f ); break;
			case 5: Buff.prolong( enemy, Weakness.class, 5f ); break;
			case 6: Buff.prolong( enemy, Vulnerable.class, 5f ); break;
			case 7: Buff.prolong( enemy, Cripple.class, 3f ); break;
			case 8: Buff.prolong( enemy, Blindness.class, 3f ); break;
			case 9: Buff.prolong( enemy, Hex.class, 5f ); break;
			case 10: {
				int gold = Random.NormalIntRange( 5, 10 ) + Dungeon.depth * 2;
				Dungeon.level.drop( new Gold( gold ), enemy.pos ).sprite.drop();
				CellEmitter.center( enemy.pos ).burst( Speck.factory( Speck.COIN ), 10 );
				break;
			}
			case 11: default:
				ElementalDamage.hit( enemy, goldDamage() * 4, new ElementalDamage.Gold() );
				CellEmitter.center( enemy.pos ).burst( Speck.factory( Speck.COIN ), 14 );
				Sample.INSTANCE.play( Assets.Sounds.HIT_STRONG, 1f, 1.1f );
				break;
		}
		Char shown = onHero ? hero : enemy;
		if (shown.sprite != null && shown.sprite.visible){
			shown.sprite.showStatus( 0xFFD45A, Messages.get( FortunaCoin.class, key ) );
		}
		Sample.INSTANCE.play( Assets.Sounds.GOLD, 0.8f, 1.3f );
	}

	@Override
	public String desc() {
		String desc = Messages.get( this, "desc" );
		if (isEquipped( Dungeon.hero )){
			desc += "\n\n" + (cursed ? Messages.get( this, "desc_cursed" ) : Messages.get( this, "desc_worn" ));
		}
		return desc + Gacha.breakNote( this );
	}

	@Override
	public ItemSprite.Glowing glowing() {
		return Gacha.LEGEND_GLOW;
	}

	public class Fortune extends ArtifactBuff {
		public FortunaCoin coin(){
			return FortunaCoin.this;
		}
	}
}
